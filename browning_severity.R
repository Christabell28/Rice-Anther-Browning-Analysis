# Run from Browning_severity using base R.
d <- read.csv("severity_counts.csv", stringsAsFactors = FALSE)
classes <- c("0%", ">0-25%", ">25-50%", ">50-75%", ">75-100%")
lines_order <- c("CSSL6","CSSL9","CSSL20","Kasalath","Nipponbare","Kitaake","CSSL1")
colors <- c("#FFF3C0","#F6D35A","#DDA144","#AF5E28","#512A17")
stopifnot(nrow(d)==175, !anyNA(d), all(d$n>=0), all(d$n==floor(d$n)),
          all(d$genotype %in% lines_order), all(d$week %in% 0:4),
          all(d$severity %in% classes), !anyDuplicated(d[1:3]))
d$total <- with(d, ave(n, genotype, week, FUN=sum))
stopifnot(all(d$total>0))
d$percent <- 100*d$n/d$total
write.csv(d,"severity_percentages.csv",row.names=FALSE)
draw <- function() {
  png("browning_severity.png",width=10,height=8,units="in",res=400)
  on.exit(dev.off())
  layout(rbind(rep(1,8),rep(2:5,each=2),rep(6,8),
               c(0,7,7,8,8,9,9,0),rep(10,8)), heights=c(.44,3,.44,3,.85))
  blank <- function() {par(mar=rep(0,4)); plot.new()}
  for (i in seq_along(lines_order)) {
    if (i %in% c(1,5)) {
      blank()
      text(0,.5,if(i==1) "B   Low callus induction" else "C   High callus induction",
           adj=0,font=2,cex=1.2)
    }
    z <- d[d$genotype==lines_order[i],]
    z$severity <- factor(z$severity,levels=classes)
    m <- xtabs(percent ~ severity + week,data=z)
    stopifnot(all(abs(colSums(m)-100)<1e-8))
    first <- i %in% c(1,5)
    par(mar=c(2.2,if(first) 3.5 else 1,1.8,.5),mgp=c(2,.45,0),tcl=-.2)
    barplot(m,col=colors,border=NA,axes=FALSE,ylim=c(0,100),yaxs="i",
            names.arg=paste0("W",0:4),cex.names=.8,main=lines_order[i])
    box(bty="u",col="grey85")
    if(first) {axis(2,at=seq(0,100,25),las=1,cex.axis=.8); mtext("Anthers (%)",2,2.3)}
  }
  blank()
  text(.5,.82,"Culture week")
  legend(.5,.29,xjust=.5,yjust=.5,legend=classes,fill=colors,border=NA,
         horiz=TRUE,bty="n",cex=.95)
}
draw()
